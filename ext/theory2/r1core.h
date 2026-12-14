/* r1core.h -- round 1 of Wizard after a WIZARD turn-up, n = 3..6 players, 60-card deck (59 unseen cards).
 * Exact integer forward induction.  Written for ext/theory2 (agent "theory2"); the counting idea
 * (a win event is a disjoint union of product events; systems of distinct representatives by
 * inclusion-exclusion over set partitions) is the one described in r1exact/wizcount.c, re-implemented here.
 *
 * Card ids: 0..51 suited (suit = id/13, rank = id%13, rank 0 is the 2, rank 12 the Ace),
 *           52..54 the three unseen Wizards, 55..58 the four Jesters.
 * Seats 0..n-1 in bidding and playing order; seat n-1 is the dealer.
 * Dealer rule: sig[c][t] = D x probability that a dealer holding card c names suit t  (integers, rows sum to D).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned long long u64; typedef long long i64; typedef __int128 i128;
#define NC 59
#define ALLC ((1ULL<<NC)-1)
#define WIZM (7ULL<<52)
#define JESM (15ULL<<55)
#define SUITEDM ((1ULL<<52)-1)
static inline u64 suitm(int s){ return 0x1FFFULL<<(13*s); }

static int n = 3; static i64 D = 12;
static i64 sig[NC][4];
static u64 bset[4][6][32][2];            /* [trump][seat][history][bid] -> cards making that bid */
static i64 CNT[4][6][32][NC], WIN[4][6][32][NC];
static i64 VAL[NC][4];                   /* dealer: sum over histories of best(cnt,win); denominator P(58,n-1) */
static int nties; static i64 mind_num = -1, mind_den = 1; static int mind_loc[4];
static i64 mindoff_num = -1, mindoff_den = 1;

/* ---- set partitions of {0..m-1}, m <= 5 */
static int np_[6], pnb[6][52], pblk[6][52][5]; static i64 pco[6][52]; static int pinit = 0;
static void pgen(int m, int pos, int *a, int mx){
    if (pos == m){
        static const i64 f[5] = {1, -1, 2, -6, 24};
        int p = np_[m]++, nb = mx + 1; i64 co = 1;
        for (int b = 0; b < nb; b++){ int mask = 0, sz = 0; for (int i = 0; i < m; i++) if (a[i] == b){ mask |= 1 << i; sz++; }
            pblk[m][p][b] = mask; co *= f[sz - 1]; }
        pnb[m][p] = nb; pco[m][p] = co; return;
    }
    for (int v = 0; v <= mx + 1; v++){ a[pos] = v; pgen(m, pos + 1, a, v > mx ? v : mx); }
}
static void pinit_(void){ if (pinit) return; for (int m = 1; m <= 5; m++){ int a[5]; a[0] = 0; np_[m] = 0; pgen(m, 1, a, 0); } pinit = 1; }

/* number of ways to pick DISTINCT cards c_q in S[q]; if widx >= 0 each way is weighted by wt[c_widx] */
static i64 sdr(int m, const u64 *S, int widx, const i64 *wt){
    if (m == 0) return 1;
    u64 in[32]; i64 v[32];
    for (int M = 1; M < (1 << m); M++){
        int lo = __builtin_ctz(M), rest = M & (M - 1);
        u64 x = rest ? (in[rest] & S[lo]) : S[lo];
        in[M] = x;
        if (widx >= 0 && ((M >> widx) & 1)){ i64 s = 0; u64 y = x; while (y){ int c = __builtin_ctzll(y); y &= y - 1; s += wt[c]; } v[M] = s; }
        else v[M] = __builtin_popcountll(x);
    }
    i64 tot = 0;
    for (int p = 0; p < np_[m]; p++){ i64 t = pco[m][p]; for (int b = 0; b < pnb[m][p] && t; b++) t *= v[pblk[m][p][b]]; tot += t; }
    return tot;
}

/* tables for seat i after history h (bit j of h = bid of seat j), trump t, GIVEN the bid sets of seats < i.
 * wt = weights on the dealer's card (NULL: none; always NULL when i is the dealer). */
static void tables_seat(int t, int i, int h, const i64 *wt, i64 *cnt, i64 *win){
    u64 T[6];
    for (int j = 0; j < n; j++) T[j] = j < i ? bset[t][j][h & ((1 << j) - 1)][(h >> j) & 1] : ALLC;
    for (int c = 0; c < NC; c++){
        u64 bc = 1ULL << c, O[5], S[5]; int os[5], m = 0, widx = -1;
        for (int j = 0; j < n; j++) if (j != i){ O[m] = T[j] & ~bc; os[m] = j; if (j == n - 1 && wt) widx = m; m++; }
        cnt[c] = sdr(m, O, widx, wt); win[c] = 0;
        if (!cnt[c]) continue;
        if (c >= 55){                                   /* Jester: wins only as leader with all Jesters */
            if (i == 0){ for (int q = 0; q < m; q++) S[q] = O[q] & JESM; win[c] = sdr(m, S, widx, wt); }
        } else if (c >= 52){                            /* Wizard: wins unless an earlier seat holds a Wizard */
            for (int q = 0; q < m; q++) S[q] = os[q] < i ? (O[q] & ~WIZM) : O[q];
            win[c] = sdr(m, S, widx, wt);
        } else {
            int s = c / 13;
            if (s == t){                                /* trump: no Wizard and no higher trump anywhere */
                u64 higher = suitm(s) & ~((2ULL << c) - 1), G = ~(WIZM | higher);
                for (int q = 0; q < m; q++) S[q] = O[q] & G;
                win[c] = sdr(m, S, widx, wt);
            } else {                                    /* plain suit: my suit must be led and mine the highest */
                u64 lower = suitm(s) & ((1ULL << c) - 1);
                u64 G = JESM | lower | (SUITEDM & ~suitm(s) & ~suitm(t));
                i64 tot = 0;
                for (int k = 0; k <= i; k++){           /* k = first seat that does not hold a Jester */
                    for (int q = 0; q < m; q++){ int j = os[q];
                        if (j < i) S[q] = j < k ? (O[q] & JESM) : (j == k ? (O[q] & lower) : (O[q] & G));
                        else S[q] = O[q] & G; }
                    tot += sdr(m, S, widx, wt);
                }
                win[c] = tot;
            }
        }
    }
}
static inline i64 best(i64 c, i64 w){ i64 a = 20 * c - 30 * w, b = 40 * w - 10 * c; return a > b ? a : b; }
static void track(i64 d, i64 den, int t, int i, int h, int c, int off){
    if (d < 0) d = -d;
    if (off){ if (mindoff_num < 0 || (i128)d * mindoff_den < (i128)mindoff_num * den){ mindoff_num = d; mindoff_den = den; } return; }
    if (mind_num < 0 || (i128)d * mind_den < (i128)mind_num * den){ mind_num = d; mind_den = den; mind_loc[0] = t; mind_loc[1] = i; mind_loc[2] = h; mind_loc[3] = c; }
}
/* forward induction for trump t under the dealer rule sig */
static void forward(int t){
    pinit_();
    i64 wt[NC]; for (int c = 0; c < NC; c++) wt[c] = sig[c][t];
    for (int i = 0; i < n; i++) for (int h = 0; h < (1 << i); h++){
        i64 *cnt = CNT[t][i][h], *win = WIN[t][i][h];
        int dead = 0; for (int j = 0; j < i; j++) if (!bset[t][j][h & ((1 << j) - 1)][(h >> j) & 1]) dead = 1;
        if (dead){ memset(cnt, 0, sizeof(i64) * NC); memset(win, 0, sizeof(i64) * NC); bset[t][i][h][0] = ALLC; bset[t][i][h][1] = 0; continue; }
        tables_seat(t, i, h, i == n - 1 ? NULL : wt, cnt, win);
        u64 s1 = 0;
        for (int c = 0; c < NC; c++) if (cnt[c] > 0){
            i64 d = 7 * win[c] - 3 * cnt[c];
            if (d > 0) s1 |= 1ULL << c;
            int off = (i == n - 1 && sig[c][t] == 0);
            if (d == 0 && !off) nties++;
            track(d, 7 * cnt[c], t, i, h, c, off);
        }
        bset[t][i][h][1] = s1; bset[t][i][h][0] = ALLC & ~s1;
    }
    for (int c = 0; c < NC; c++){ i64 v = 0; for (int h = 0; h < (1 << (n - 1)); h++) v += best(CNT[t][n - 1][h][c], WIN[t][n - 1][h][c]); VAL[c][t] = v; }
}
static void solve_all(void){ nties = 0; mind_num = -1; mindoff_num = -1; for (int t = 0; t < 4; t++) forward(t); }
static i128 gcd128(i128 a, i128 b){ if (a < 0) a = -a; if (b < 0) b = -b; while (b){ i128 r = a % b; a = b; b = r; } return a; }
static void pr128(FILE *f, i128 x){ if (x < 0){ fputc('-', f); x = -x; } char buf[64]; int k = 0; if (!x) buf[k++] = '0'; while (x){ buf[k++] = '0' + (int)(x % 10); x /= 10; } while (k) fputc(buf[--k], f); }
static void prfrac(FILE *f, i128 a, i128 b){ i128 g = gcd128(a, b); if (!g) g = 1; a /= g; b /= g; if (b < 0){ a = -a; b = -b; } pr128(f, a); if (b != 1){ fputc('/', f); pr128(f, b); } }
static i64 perm(int a, int k){ i64 r = 1; for (int i = 0; i < k; i++) r *= a - i; return r; }
/* seat value numerators over the denominator D * P(59,n) */
static void seat_values(i128 *num){
    for (int i = 0; i < n; i++){ i128 s = 0;
        for (int t = 0; t < 4; t++){
            if (i < n - 1){ for (int h = 0; h < (1 << i); h++) for (int c = 0; c < NC; c++) s += best(CNT[t][i][h][c], WIN[t][i][h][c]); }
            else for (int c = 0; c < NC; c++) s += (i128)sig[c][t] * VAL[c][t];
        }
        num[i] = s; }
}
