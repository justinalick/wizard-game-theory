/* wz2.c -- FINDER for task 3: pure Nash equilibria of three-player Wizard at hand size two on a small deck,
 * round objective, in the subgame that follows one given turned-up card (the turn-up is public before any
 * decision, so the round is a disjoint union of these subgames).
 * Method: exact best-response dynamics in pure strategies. All payoffs are integers and chance is uniform over
 * deals, so every comparison is an exact integer comparison of payoff sums over deals.
 * Rules: ../../shared/wizard.h (the project's one rule implementation). The verifier verify_ne.py has its own.
 *
 * compile: gcc -O3 -march=native -DWIZ_NS=2 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1 -o wz2_2221 wz2.c
 * usage:   wz2 TURNUP NSEEDS TIEMODE [dump-prefix] [maxdump] [seed0] [early] [maxrounds]
 *   TIEMODE at information sets where the mover is indifferent: 0 keep the current action, 1 lowest action,
 *           2 highest action, 3 random.   Start profiles are uniformly random pure strategies (seeded).
 * Seats: 0 leads and bids first, 2 is the dealer. Strategy tables:
 *   trumpS[hand]                      dealer's suit when a Wizard is turned up
 *   bidS[seat][hand][trump][history]  history = earlier bids
 *   playS[seat][hand][trump][bids][cards already played in trick 1] -> 0/1 = lower/higher card id of the hand
 *   (only consulted when both cards are legal; trick 2 is forced)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../shared/wizard.h"
#define K WIZ_NC
#define NS WIZ_NS
#define NTR (NS + 1)
#define NPREV (K * K)
typedef struct { int who, tau, bid, act; } Ov;
static int U, fixedTrump, ndeals, npairs, pairidx[K][K], paira[64], pairb[64];
static unsigned char (*deal)[6];
static unsigned char trumpS[64], bidS[3][64][NTR][9], *playS[3];
static size_t PSZ;
static inline int pkeyf(int hand, int tr, int bids, int prev){ return ((hand * NTR + tr) * 27 + bids) * NPREV + prev; }
static unsigned long long rs = 88172645463325252ULL;
static inline unsigned rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }

/* play one deal; returns the P-level key of player ov.who if he had a choice in trick 1, else -1 */
static int simulate(int d, Ov ov, int *pay, int *trOut, int *bidsOut){
    const unsigned char *dl = deal[d]; int hand[3][2], hi[3];
    for (int i = 0; i < 3; i++){ hand[i][0] = dl[2 * i]; hand[i][1] = dl[2 * i + 1]; hi[i] = pairidx[hand[i][0]][hand[i][1]]; }
    int tr = fixedTrump; if (tr == -2) tr = (ov.who == 2 && ov.tau >= 0) ? ov.tau : trumpS[hi[2]];
    int trump = tr == NS ? WIZ_NOTRUMP : tr, b[3];
    b[0] = (ov.who == 0 && ov.bid >= 0) ? ov.bid : bidS[0][hi[0]][tr][0];
    b[1] = (ov.who == 1 && ov.bid >= 0) ? ov.bid : bidS[1][hi[1]][tr][b[0]];
    b[2] = (ov.who == 2 && ov.bid >= 0) ? ov.bid : bidS[2][hi[2]][tr][b[0] * 3 + b[1]];
    int bids = b[0] * 9 + b[1] * 3 + b[2], prev = 0, played[3], mykey = -1;
    wiz_trick t; wiz_trick_init(&t);
    for (int i = 0; i < 3; i++){
        wiz_set h = ((wiz_set)1 << hand[i][0]) | ((wiz_set)1 << hand[i][1]), L = wiz_legal(h, t.led); int a;
        if (L == h){ int key = pkeyf(hi[i], tr, bids, prev);
            if (ov.who == i){ mykey = key; a = ov.act >= 0 ? ov.act : playS[i][key]; } else a = playS[i][key]; }
        else a = (L >> hand[i][0]) & 1 ? 0 : 1;
        played[i] = a; wiz_trick_play(&t, hand[i][a]);
        prev = i == 0 ? hand[0][a] : prev * K + hand[i][a];
    }
    int w1 = wiz_trick_winner(&t, trump); wiz_trick t2; wiz_trick_init(&t2);
    for (int j = 0; j < 3; j++){ int s = (w1 + j) % 3; wiz_trick_play(&t2, hand[s][1 - played[s]]); }
    int w2 = (w1 + wiz_trick_winner(&t2, trump)) % 3, tk[3] = {0, 0, 0}; tk[w1]++; tk[w2]++;
    for (int i = 0; i < 3; i++) pay[i] = wiz_score(b[i], tk[i]);
    if (trOut) *trOut = tr; if (bidsOut) *bidsOut = bids;
    return mykey;
}
static long long value_of(int i){ long long s = 0; int pay[3]; Ov no = {-1, -1, -1, -1}; for (int d = 0; d < ndeals; d++){ simulate(d, no, pay, 0, 0); s += pay[i]; } return s; }
static void values(long long *v){ v[0] = v[1] = v[2] = 0; int pay[3]; Ov no = {-1, -1, -1, -1}; for (int d = 0; d < ndeals; d++){ simulate(d, no, pay, 0, 0); for (int i = 0; i < 3; i++) v[i] += pay[i]; } }

static int *Q0, *Q1, *touched, ntouched; static unsigned char *mark;
static int partial = 100, randorder = 0;   /* WZ2_PARTIAL=p: adopt a changed action with probability p%; WZ2_RANDORDER=1: random player order */
static inline int keepcur(int a, int cur){ return (a != cur && partial < 100 && (int)(rnd() % 100) >= partial) ? cur : a; }
static int choose(const long long *q, int na, int cur, int mode){
    long long mx = q[0]; for (int a = 1; a < na; a++) if (q[a] > mx) mx = q[a];
    if (mode == 0 && q[cur] == mx) return cur;
    if (mode == 1 || mode == 0){ for (int a = 0; a < na; a++) if (q[a] == mx) return a; }
    if (mode == 2){ for (int a = na - 1; a >= 0; a--) if (q[a] == mx) return a; }
    int c = 0, pick = 0; for (int a = 0; a < na; a++) if (q[a] == mx){ c++; if (rnd() % c == 0) pick = a; } return pick;
}
/* exact best response of player i (bottom-up over his three decision levels); returns 1 if it strictly improves */
static int br_update(int i, int mode, long long *brv){
    long long cur = value_of(i); int pay[3], tr, bids;
    unsigned char bt[64], (*bb)[NTR][9] = malloc(sizeof(bidS[0])), *bp = malloc(PSZ);
    memcpy(bt, trumpS, 64); memcpy(bb, bidS[i], sizeof(bidS[0])); memcpy(bp, playS[i], PSZ);
    int ntau = (i == 2 && fixedTrump == -2) ? NS : 1;
    /* level P */
    ntouched = 0;
    for (int d = 0; d < ndeals; d++) for (int ta = 0; ta < ntau; ta++) for (int be = 0; be < 3; be++){
        Ov ov = {i, ntau > 1 ? ta : -1, be, 0}; int key = simulate(d, ov, pay, 0, 0); if (key < 0) continue;
        if (!mark[key]){ mark[key] = 1; touched[ntouched++] = key; Q0[key] = Q1[key] = 0; }
        Q0[key] += pay[i]; ov.act = 1; simulate(d, ov, pay, 0, 0); Q1[key] += pay[i];
    }
    for (int k = 0; k < ntouched; k++){ int key = touched[k]; long long q[2] = {Q0[key], Q1[key]}; playS[i][key] = (unsigned char)keepcur(choose(q, 2, playS[i][key], mode), playS[i][key]); mark[key] = 0; }
    /* level B */
    static long long QB[64][NTR][9][3]; static unsigned char seenB[64][NTR][9]; memset(QB, 0, sizeof QB); memset(seenB, 0, sizeof seenB);
    for (int d = 0; d < ndeals; d++) for (int ta = 0; ta < ntau; ta++) for (int be = 0; be < 3; be++){
        Ov ov = {i, ntau > 1 ? ta : -1, be, -1}; simulate(d, ov, pay, &tr, &bids);
        int hi = pairidx[deal[d][2 * i]][deal[d][2 * i + 1]], hist = i == 0 ? 0 : i == 1 ? bids / 9 : bids / 3;
        QB[hi][tr][hist][be] += pay[i]; seenB[hi][tr][hist] = 1;
    }
    for (int h = 0; h < npairs; h++) for (int t = 0; t < NTR; t++) for (int hs = 0; hs < 9; hs++) if (seenB[h][t][hs]) bidS[i][h][t][hs] = (unsigned char)keepcur(choose(QB[h][t][hs], 3, bidS[i][h][t][hs], mode), bidS[i][h][t][hs]);
    /* level T */
    if (ntau > 1){ static long long QT[64][4]; static unsigned char seenT[64]; memset(QT, 0, sizeof QT); memset(seenT, 0, sizeof seenT);
        for (int d = 0; d < ndeals; d++) for (int ta = 0; ta < NS; ta++){ Ov ov = {i, ta, -1, -1}; simulate(d, ov, pay, 0, 0); int hi = pairidx[deal[d][4]][deal[d][5]]; QT[hi][ta] += pay[i]; seenT[hi] = 1; }
        for (int h = 0; h < npairs; h++) if (seenT[h]) trumpS[h] = (unsigned char)keepcur(choose(QT[h], NS, trumpS[h], mode), trumpS[h]); }
    long long nv = value_of(i); if (brv) *brv = nv;
    int improved = nv > cur;
    if (nv < cur){ fprintf(stderr, "BR error: %lld < %lld\n", nv, cur); exit(9); }
    if (!improved){ memcpy(trumpS, bt, 64); memcpy(bidS[i], bb, sizeof(bidS[0])); memcpy(playS[i], bp, PSZ); }
    free(bb); free(bp); return improved;
}
static void cname(int c, char *s){ if (c < WIZ_NSUITED) sprintf(s, "%c%d", 'a' + c / WIZ_NR, c % WIZ_NR + 1); else if (wiz_is_wizard(c)) sprintf(s, "W%d", c - WIZ_NSUITED + 1); else sprintf(s, "J%d", c - WIZ_NSUITED - WIZ_NW + 1); }
static const char *trname(int tr){ static char b[8]; if (tr == NS) return "none"; sprintf(b, "%c", 'a' + tr); return b; }
/* write every information set that can be reached when at most one player deviates */
static void dump(const char *fn, const long long *v){
    FILE *f = fopen(fn, "w"); if (!f) return; char s1[8], s2[8], s3[8], s4[8];
    cname(U, s1); fprintf(f, "deck %d %d %d %d\nturnup %s\nvalues %lld %lld %lld / %d\n", WIZ_NS, WIZ_NR, WIZ_NW, WIZ_NJ, s1, v[0], v[1], v[2], ndeals);
    unsigned char *seenP[3]; for (int i = 0; i < 3; i++) seenP[i] = calloc(PSZ, 1);
    static unsigned char sB[3][64][NTR][9], sT[64]; memset(sB, 0, sizeof sB); memset(sT, 0, sizeof sT);
    for (int who = -1; who < 3; who++){ int ntau = (who == 2 && fixedTrump == -2) ? NS : 1;
      for (int d = 0; d < ndeals; d++) for (int ta = 0; ta < ntau; ta++) for (int be = (who < 0 ? -1 : 0); be < (who < 0 ? 0 : 3); be++) for (int ac = (who < 0 ? -1 : 0); ac < (who < 0 ? 0 : 2); ac++){
        Ov ov = {who, ntau > 1 ? ta : -1, be, ac}; int pay[3], tr, bids; simulate(d, ov, pay, &tr, &bids);
        const unsigned char *dl = deal[d]; int hi[3]; for (int i = 0; i < 3; i++) hi[i] = pairidx[dl[2 * i]][dl[2 * i + 1]];
        if (fixedTrump == -2) sT[hi[2]] = 1;
        int b[3] = {bids / 9, bids / 3 % 3, bids % 3}; sB[0][hi[0]][tr][0] = 1; sB[1][hi[1]][tr][b[0]] = 1; sB[2][hi[2]][tr][b[0] * 3 + b[1]] = 1;
        /* replay trick 1 to collect the P keys */
        wiz_trick t; wiz_trick_init(&t); int prev = 0;
        for (int i = 0; i < 3; i++){ wiz_set h = ((wiz_set)1 << dl[2 * i]) | ((wiz_set)1 << dl[2 * i + 1]), L = wiz_legal(h, t.led); int a;
            if (L == h){ int key = pkeyf(hi[i], tr, bids, prev); seenP[i][key] = 1; a = (who == i && ac >= 0) ? ac : playS[i][key]; } else a = (L >> dl[2 * i]) & 1 ? 0 : 1;
            wiz_trick_play(&t, dl[2 * i + a]); prev = i == 0 ? dl[a] : prev * K + dl[2 * i + a]; }
      } }
    for (int h = 0; h < npairs; h++) if (sT[h]){ cname(paira[h], s1); cname(pairb[h], s2); fprintf(f, "T %s.%s %s\n", s1, s2, trname(trumpS[h])); }
    for (int i = 0; i < 3; i++) for (int h = 0; h < npairs; h++) for (int t = 0; t < NTR; t++) for (int hs = 0; hs < 9; hs++) if (sB[i][h][t][hs]){
        cname(paira[h], s1); cname(pairb[h], s2); char hist[4] = "-"; if (i == 1) sprintf(hist, "%d", hs); if (i == 2) sprintf(hist, "%d%d", hs / 3, hs % 3);
        fprintf(f, "B %d %s.%s %s %s %d\n", i, s1, s2, trname(t), hist, bidS[i][h][t][hs]); }
    for (int i = 0; i < 3; i++) for (size_t key = 0; key < PSZ; key++) if (seenP[i][key]){
        int prev = key % NPREV, bids = key / NPREV % 27, t = key / NPREV / 27 % NTR, h = key / NPREV / 27 / NTR;
        cname(paira[h], s1); cname(pairb[h], s2); char pv[20] = "-";
        if (i == 1){ cname(prev, s3); sprintf(pv, "%s", s3); } if (i == 2){ cname(prev / K, s3); cname(prev % K, s4); sprintf(pv, "%s,%s", s3, s4); }
        char pc[8]; cname(playS[i][key] ? pairb[h] : paira[h], pc);
        fprintf(f, "P %d %s.%s %s %d%d%d %s %s\n", i, s1, s2, trname(t), bids / 9, bids / 3 % 3, bids % 3, pv, pc); }
    fclose(f); for (int i = 0; i < 3; i++) free(seenP[i]);
}
int main(int argc, char **argv){
    if (argc < 4){ fprintf(stderr, "usage: wz2 TURNUP NSEEDS TIEMODE [dump-prefix] [maxdump] [seed0]\n"); return 1; }
    U = atoi(argv[1]); int nseeds = atoi(argv[2]), mode = atoi(argv[3]); const char *pre = argc > 4 ? argv[4] : NULL; int maxdump = argc > 5 ? atoi(argv[5]) : 4; int seed0 = argc > 6 ? atoi(argv[6]) : 1; int early = argc > 7 ? atoi(argv[7]) : 0; int maxr = argc > 8 ? atoi(argv[8]) : 300;   /* early=1: stop once maxdump distinct equilibria are written */
    int nrun = 0;
    if (getenv("WZ2_PARTIAL")) partial = atoi(getenv("WZ2_PARTIAL")); if (getenv("WZ2_RANDORDER")) randorder = atoi(getenv("WZ2_RANDORDER"));
    fixedTrump = U < WIZ_NSUITED ? U / WIZ_NR : (wiz_is_wizard(U) ? -2 : NS);
    for (int a = 0; a < K; a++) for (int b = a + 1; b < K; b++){ paira[npairs] = a; pairb[npairs] = b; pairidx[a][b] = pairidx[b][a] = npairs++; }
    deal = malloc(sizeof(unsigned char[6]) * 20000);
    for (int a = 0; a < npairs; a++) for (int b = 0; b < npairs; b++) for (int c = 0; c < npairs; c++){
        int x[6] = {paira[a], pairb[a], paira[b], pairb[b], paira[c], pairb[c]}; wiz_set m = 0; int ok = 1;
        for (int q = 0; q < 6; q++){ if (x[q] == U || ((m >> x[q]) & 1)) ok = 0; m |= (wiz_set)1 << x[q]; }
        if (ok){ for (int q = 0; q < 6; q++) deal[ndeals][q] = (unsigned char)x[q]; ndeals++; } }
    PSZ = (size_t)npairs * NTR * 27 * NPREV; for (int i = 0; i < 3; i++) playS[i] = malloc(PSZ);
    Q0 = malloc(PSZ * sizeof(int)); Q1 = malloc(PSZ * sizeof(int)); touched = malloc(PSZ * sizeof(int)); mark = calloc(PSZ, 1);
    char un[8]; cname(U, un);
    long long found[256][3]; int cnt[256], nf = 0, nconv = 0, ndump = 0; long long totrounds = 0;
    for (int sd = seed0; sd < seed0 + nseeds; sd++){
        rs = 88172645463325252ULL ^ ((unsigned long long)sd * 0x9E3779B97F4A7C15ULL); for (int q = 0; q < 20; q++) rnd();
        for (int h = 0; h < 64; h++) trumpS[h] = (unsigned char)(rnd() % NS);
        for (int i = 0; i < 3; i++){ for (int h = 0; h < 64; h++) for (int t = 0; t < NTR; t++) for (int hs = 0; hs < 9; hs++) bidS[i][h][t][hs] = (unsigned char)(rnd() % 3);
            for (size_t q = 0; q < PSZ; q++) playS[i][q] = (unsigned char)(rnd() & 1); }
        if (early && pre && ndump >= maxdump) break;
        nrun++;
        int conv = 0, r;
        for (r = 0; r < maxr; r++){ int imp = 0, ord[3] = {0, 1, 2};
            if (randorder) for (int q = 2; q > 0; q--){ int z = rnd() % (q + 1), tmp = ord[q]; ord[q] = ord[z]; ord[z] = tmp; }
            for (int i = 0; i < 3; i++) imp |= br_update(ord[i], mode, 0);
            if (!imp){ if (partial == 100){ conv = 1; break; }
                int sp = partial, imp2 = 0; partial = 100; for (int i = 0; i < 3; i++) imp2 |= br_update(i, mode, 0); partial = sp;   /* full best responses decide */
                if (!imp2){ conv = 1; break; } } }
        totrounds += r;
        if (!conv) continue;
        nconv++; long long v[3]; values(v); int j;
        for (j = 0; j < nf; j++) if (found[j][0] == v[0] && found[j][1] == v[1] && found[j][2] == v[2]) break;
        if (j == nf && nf < 256){ found[nf][0] = v[0]; found[nf][1] = v[1]; found[nf][2] = v[2]; cnt[nf] = 0; nf++;
            if (pre && ndump < maxdump){ char fn[256]; sprintf(fn, "%s_u%s_m%d_%d.txt", pre, un, mode, ndump++); dump(fn, v); } }
        if (j < 256) cnt[j]++;
    }
    printf("deck %dx%d+%dW+%dJ (%d cards) turn-up %s: %d deals; tie mode %d; %d of %d starts reached a pure Nash equilibrium (mean rounds %.1f); distinct value vectors: %d\n",
           WIZ_NS, WIZ_NR, WIZ_NW, WIZ_NJ, K, un, ndeals, mode, nconv, nrun, (double)totrounds / (nrun ? nrun : 1), nf);
    for (int j = 0; j < nf; j++) printf("   sums %lld %lld %lld  = %.5f %.5f %.5f   (%d starts)\n", found[j][0], found[j][1], found[j][2], (double)found[j][0] / ndeals, (double)found[j][1] / ndeals, (double)found[j][2] / ndeals, cnt[j]);
    return 0;
}
