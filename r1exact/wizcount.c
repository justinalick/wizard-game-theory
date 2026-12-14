/* wizcount.c -- exact counting primitive for ROUND 1 of Wizard (one card per player).
 *
 * Card ids as in ../shared/wizard.h: suited = suit*13+rank (rank 0 = "2" ... 12 = Ace),
 * Wizards 52..55, Jesters 56..59.  Seats are 0-indexed here (seat 0 leads, seat n-1 = dealer).
 *
 * seat_tables(n, trump, T, w, seat, cnt, win):
 *   T[j]  = bitmask of the cards seat j may hold (the turned-up card must already be removed).
 *   w     = NULL, or 60 non-negative integer weights applied to the DEALER's card (seat n-1).
 *           The weights are ignored when seat == n-1 (the dealer's own posterior is unweighted).
 *   For every own card c in T[seat]:
 *     cnt[c] = sum over all ways to give DISTINCT cards c_j in T[j]\{c} to the other seats of w[c_{n-1}]
 *     win[c] = the same sum restricted to deals in which `seat` wins the trick.
 *
 * Method: the win event is a disjoint union of "product" events (c_j in G_j for all j):
 *   own Wizard : no Wizard in an earlier seat;
 *   own Jester : seat 0 and all others hold Jesters;
 *   own trump  : nobody holds a Wizard or a higher trump;
 *   own plain  : for k = 0..seat: the first k seats hold Jesters, seat k (if k < seat) holds a LOWER card
 *                of my suit, and everybody else holds a Jester, a lower card of my suit or a card of a
 *                third (non-trump) suit.
 * The number of systems of distinct representatives of m <= 5 sets is obtained by Moebius inversion on the
 * partition lattice:  SDR = sum over set partitions P of prod_{B in P} (-1)^(|B|-1) (|B|-1)! * |cap_{j in B} S_j|
 * (weighted version: the block containing the dealer contributes the w-weighted size).
 */
#include <stdint.h>
#include <string.h>
typedef uint64_t u64; typedef int64_t i64;
#define WIZMASK (0xFULL<<52)
#define JESMASK (0xFULL<<56)
#define SUITED  ((1ULL<<52)-1)
static inline u64 suitmask(int s){ return 0x1FFFULL << (13*s); }

static int inited = 0, npart[6], pnb[6][52], pblk[6][52][5];
static i64 pcoef[6][52];
static void genrec(int m, int pos, int *a, int mx){
    if (pos == m){
        int p = npart[m]++, nb = mx+1; i64 coef = 1; static const i64 f[5] = {1,-1,2,-6,24};
        for (int b = 0; b < nb; b++){ int mask = 0, sz = 0; for (int i = 0; i < m; i++) if (a[i]==b){ mask |= 1<<i; sz++; }
            pblk[m][p][b] = mask; coef *= f[sz-1]; }
        pnb[m][p] = nb; pcoef[m][p] = coef; return;
    }
    for (int v = 0; v <= mx+1; v++){ a[pos] = v; genrec(m, pos+1, a, v > mx ? v : mx); }
}
static void init(void){
    if (inited) return;
    for (int m = 1; m <= 5; m++){ int a[5]; npart[m] = 0; a[0] = 0; genrec(m, 1, a, 0); }
    inited = 1;
}
/* number (weighted) of injective choices c_k in S[k], k < m */
static i64 sdr(int m, const u64 *S, int wseat, const i64 *wv, const u64 *wm, int nw){
    if (m == 0) return 1;
    u64 inter[32]; i64 val[32]; int full = 1<<m;
    for (int k = 0; k < m; k++) if (!S[k]) return 0;
    for (int M = 1; M < full; M++){
        int low = __builtin_ctz(M), rest = M & (M-1);
        u64 x = rest ? (inter[rest] & S[low]) : S[low];
        inter[M] = x;
        if (wseat >= 0 && ((M >> wseat) & 1)){ i64 v = 0; for (int k = 0; k < nw; k++) v += wv[k]*(i64)__builtin_popcountll(x & wm[k]); val[M] = v; }
        else val[M] = __builtin_popcountll(x);
    }
    i64 tot = 0;
    for (int p = 0; p < npart[m]; p++){
        i64 t = pcoef[m][p];
        for (int b = 0; b < pnb[m][p] && t; b++) t *= val[pblk[m][p][b]];
        tot += t;
    }
    return tot;
}
void seat_tables(int n, int trump, const u64 *T, const i64 *w, int seat, i64 *cnt, i64 *win){
    init();
    int nw = 0, wseat = -1; i64 wv[60]; u64 wm[60];
    if (w && seat != n-1){
        wseat = n-2;                       /* index of the dealer in the list of the other seats */
        for (int c = 0; c < 60; c++){ if (!w[c]) continue; int k; for (k = 0; k < nw; k++) if (wv[k]==w[c]) break;
            if (k == nw){ wv[nw] = w[c]; wm[nw] = 0; nw++; } wm[k] |= 1ULL<<c; }
    }
    for (int c = 0; c < 60; c++){
        cnt[c] = win[c] = 0;
        if (!((T[seat] >> c) & 1)) continue;
        u64 O[5], S[5]; int os[5], m = 0;
        for (int j = 0; j < n; j++) if (j != seat){ O[m] = T[j] & ~(1ULL<<c); os[m] = j; m++; }
        cnt[c] = sdr(m, O, wseat, wv, wm, nw);
        if (!cnt[c]) continue;
        if (c >= 56){                                   /* Jester */
            if (seat == 0){ for (int q = 0; q < m; q++) S[q] = O[q] & JESMASK; win[c] = sdr(m, S, wseat, wv, wm, nw); }
        } else if (c >= 52){                            /* Wizard */
            for (int q = 0; q < m; q++) S[q] = os[q] < seat ? (O[q] & ~WIZMASK) : O[q];
            win[c] = sdr(m, S, wseat, wv, wm, nw);
        } else {
            int s = c/13;
            if (s == trump){
                u64 higher = suitmask(s) & ~((2ULL<<c)-1);
                u64 G = ~(WIZMASK | higher);
                for (int q = 0; q < m; q++) S[q] = O[q] & G;
                win[c] = sdr(m, S, wseat, wv, wm, nw);
            } else {
                u64 lower = suitmask(s) & ((1ULL<<c)-1);
                u64 G = JESMASK | lower | (SUITED & ~suitmask(s) & ~(trump >= 0 ? suitmask(trump) : 0ULL));
                i64 tot = 0;
                for (int k = 0; k <= seat; k++){        /* k = number of leading Jesters */
                    for (int q = 0; q < m; q++){
                        if (os[q] < seat) S[q] = q < k ? (O[q] & JESMASK) : (q == k ? (O[q] & lower) : (O[q] & G));
                        else S[q] = O[q] & G;
                    }
                    tot += sdr(m, S, wseat, wv, wm, nw);
                }
                win[c] = tot;
            }
        }
    }
}
