/* r1verify.c -- VERIFIER (independent of r1core.h / r1eq.c: no inclusion-exclusion, no forward induction).
 * Reads a profile file written by r1eq (dealer rule + every bid) and checks by BRUTE FORCE over ordered deals,
 * in 64-bit integer counts, that it is an equilibrium of round 1 after a Wizard turn-up:
 *   (i)  at every information set that has positive probability the bid is a best response at the exact posterior;
 *   (ii) no dealer type gains by naming another suit (then bidding optimally after hearing the bids);
 * and computes the exact seat values.
 *
 * usage: r1verify PROFILE [naive]
 *   default: enumerate the ordered cards of seats 1..n-1 and treat the dealer's card in aggregate
 *            (the set of dealer cards that beat a partial trick depends only on the trick's state);
 *   naive:   enumerate the cards of all n seats and call a stand-alone trick-winner function (slow; n <= 5).
 * The two modes share only the file reader and the final report; their tables are compared with `cmp`.
 *
 * Cards: 0..51 suited (suit = id/13, rank = id%13), 52..54 Wizards, 55..58 Jesters. Seat 0 leads; seat n-1 deals.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64; typedef long long i64; typedef __int128 i128;
#define NC 59
static int n; static i64 D; static i64 sig[NC][4]; static u64 one[4][6][32];
/* accumulators for the current trump */
static i64 cw[6][32][NC], ww[6][32][NC], c0[6][32][NC];     /* seats 0..n-2: weighted count, weighted wins, plain count */
static i64 cd[32][NC], wd[32][NC];                           /* dealer: plain count and wins by (history, own card) */
static inline int isW(int c){ return c >= 52 && c < 55; }
static inline int isJ(int c){ return c >= 55; }

/* stand-alone trick rule, from shared/RULES.md: first Wizard; else highest trump; else highest card of the led suit
 * (suit of the first non-Jester card); only Jesters: the first one. */
static int winner(const int *c, int m, int trump){
    for (int i = 0; i < m; i++) if (isW(c[i])) return i;
    int led = -1; for (int i = 0; i < m; i++) if (!isJ(c[i])){ led = c[i] / 13; break; }
    if (led < 0) return 0;
    int bi = -1, br = -1;
    for (int i = 0; i < m; i++) if (c[i] < 52 && c[i] / 13 == trump && c[i] % 13 > br){ br = c[i] % 13; bi = i; }
    if (bi >= 0) return bi;
    for (int i = 0; i < m; i++) if (c[i] < 52 && c[i] / 13 == led && c[i] % 13 > br){ br = c[i] % 13; bi = i; }
    return bi;
}
static void run_naive(int t){
    int c[6];
    #define LOOP(k) for (c[k] = 0; c[k] < NC; c[k]++)
    i64 total = 1; for (int k = 0; k < n; k++) total *= NC;
    for (i64 code = 0; code < total; code++){
        i64 x = code; u64 used = 0; int ok = 1;
        for (int k = 0; k < n; k++){ c[k] = (int)(x % NC); x /= NC; if ((used >> c[k]) & 1){ ok = 0; break; } used |= 1ULL << c[k]; }
        if (!ok) continue;
        int h = 0; for (int k = 0; k < n - 1; k++) if ((one[t][k][h] >> c[k]) & 1) h |= 1 << k;
        int wn = winner(c, n, t); i64 w = sig[c[n - 1]][t];
        for (int k = 0; k < n - 1; k++){ int hk = h & ((1 << k) - 1); cw[k][hk][c[k]] += w; c0[k][hk][c[k]] += 1; if (wn == k) ww[k][hk][c[k]] += w; }
        cd[h][c[n - 1]] += 1; if (wn == n - 1) wd[h][c[n - 1]] += 1;
    }
}
/* ---- aggregated mode */
static int T; static i64 wt[NC], Wtot, wWiz, wTrumpAbove[14], wTrumpAll, wLedAbove[4][14], wNonJ;
static i64 Nh[32], usedh[32][NC], Mh[32][68];
static u64 Bmask[68];
static int pc[6];
/* state: wiz = a Wizard has been played; bt = highest trump rank so far (-1); led = led suit (-1); bl = highest led rank; cur = seat winning so far */
static void rec(int k, u64 used, int h, i64 wused, int wiz, int bt, int led, int bl, int cur){
    int last = (k == n - 2);
    i64 loc_cnt = 0, loc_c0 = 0, loc_win[6] = {0, 0, 0, 0, 0, 0}, loc_n[2] = {0, 0};
    for (int c = 0; c < NC; c++){
        if ((used >> c) & 1) continue;
        int wiz2 = wiz, bt2 = bt, led2 = led, bl2 = bl, cur2 = cur;
        if (!wiz2){
            if (isW(c)){ wiz2 = 1; cur2 = k; }
            else if (!isJ(c)){
                int s = c / 13, r = c % 13;
                if (led2 < 0){ led2 = s; if (s != T){ bl2 = r; if (bt2 < 0) cur2 = k; } }
                else if (s == led2 && s != T && bt2 < 0 && r > bl2){ bl2 = r; cur2 = k; }
                if (s == T && r > bt2){ bt2 = r; cur2 = k; }
            }
        }
        int b = (int)((one[T][k][h] >> c) & 1), h2 = h | (b << k);
        if (!last){ pc[k] = c; rec(k + 1, used | (1ULL << c), h2, wused + wt[c], wiz2, bt2, led2, bl2, cur2); continue; }
        /* leaf: seats 0..n-2 placed, dealer in aggregate */
        i64 wrem = Wtot - wused - wt[c], wb; int st;
        if (wiz2){ wb = 0; st = 0; }
        else if (bt2 >= 0){ wb = wWiz + wTrumpAbove[bt2]; st = 1 + bt2; }
        else if (led2 >= 0){ wb = wWiz + wTrumpAll + wLedAbove[led2][bl2]; st = 14 + led2 * 13 + bl2; }
        else { wb = wNonJ; st = 67; }
        loc_cnt += wrem; loc_c0++; loc_win[cur2] += wrem - wb;
        cw[k][h][c] += wrem; c0[k][h][c] += 1; if (cur2 == k) ww[k][h][c] += wrem - wb;
        loc_n[b]++; usedh[h2][c]++; Mh[h2][st]++;
    }
    if (last){
        for (int j = 0; j < k && j < 5; j++){ int hj = h & ((1 << j) - 1); cw[j][hj][pc[j]] += loc_cnt; c0[j][hj][pc[j]] += loc_c0; ww[j][hj][pc[j]] += loc_win[j]; }
        for (int b = 0; b < 2; b++){ int h2 = h | (b << k); Nh[h2] += loc_n[b]; for (int j = 0; j < k && j < 5; j++) usedh[h2][pc[j]] += loc_n[b]; }
    }
}
static void run_agg(int t){
    T = t; Wtot = wWiz = wTrumpAll = wNonJ = 0; memset(wTrumpAbove, 0, sizeof wTrumpAbove); memset(wLedAbove, 0, sizeof wLedAbove);
    memset(Nh, 0, sizeof Nh); memset(usedh, 0, sizeof usedh); memset(Mh, 0, sizeof Mh); memset(Bmask, 0, sizeof Bmask);
    for (int c = 0; c < NC; c++){ wt[c] = sig[c][t]; Wtot += wt[c]; if (isW(c)) wWiz += wt[c]; if (!isJ(c)) wNonJ += wt[c]; if (c < 52 && c / 13 == t) wTrumpAll += wt[c]; }
    for (int r = 0; r < 13; r++){ for (int r2 = r + 1; r2 < 13; r2++) wTrumpAbove[r] += wt[t * 13 + r2];
        for (int s = 0; s < 4; s++) for (int r2 = r + 1; r2 < 13; r2++) wLedAbove[s][r] += wt[s * 13 + r2]; }
    u64 WZ = 7ULL << 52, TR = 0x1FFFULL << (13 * t);
    Bmask[0] = 0; Bmask[67] = (1ULL << 55) - 1;
    for (int r = 0; r < 13; r++){ u64 above = 0; for (int r2 = r + 1; r2 < 13; r2++) above |= 1ULL << (t * 13 + r2); Bmask[1 + r] = WZ | above;
        for (int s = 0; s < 4; s++){ u64 ab = 0; for (int r2 = r + 1; r2 < 13; r2++) ab |= 1ULL << (s * 13 + r2); Bmask[14 + s * 13 + r] = WZ | TR | ab; } }
    rec(0, 0, 0, 0, 0, -1, -1, -1, 0);
    for (int h = 0; h < (1 << (n - 1)); h++) for (int c = 0; c < NC; c++){
        cd[h][c] = Nh[h] - usedh[h][c]; i64 w = 0;
        for (int st = 0; st < 68; st++) if (Mh[h][st] && ((Bmask[st] >> c) & 1)) w += Mh[h][st];
        wd[h][c] = w;                    /* a card that beats the partial trick cannot be one of its cards */
    }
}
static i128 g128(i128 a, i128 b){ if (a < 0) a = -a; if (b < 0) b = -b; while (b){ i128 r = a % b; a = b; b = r; } return a; }
static void pr128(i128 x){ if (x < 0){ putchar('-'); x = -x; } char buf[64]; int k = 0; if (!x) buf[k++] = '0'; while (x){ buf[k++] = '0' + (int)(x % 10); x /= 10; } while (k) putchar(buf[--k]); }
static void prfrac(i128 a, i128 b){ i128 g = g128(a, b); if (!g) g = 1; a /= g; b /= g; pr128(a); if (b != 1){ putchar('/'); pr128(b); } }
static inline i64 best(i64 c, i64 w){ i64 a = 20 * c - 30 * w, b = 40 * w - 10 * c; return a > b ? a : b; }
int main(int argc, char **argv){
    if (argc < 2) return 1;
    int naive = argc > 2 && !strcmp(argv[2], "naive"); const char *dump = argc > 3 ? argv[3] : NULL;
    FILE *f = fopen(argv[1], "r"); if (!f) return 2;
    if (fscanf(f, "%d %lld", &n, &D) != 2) return 2;
    for (int c = 0; c < NC; c++){ if (fscanf(f, "%lld %lld %lld %lld", &sig[c][0], &sig[c][1], &sig[c][2], &sig[c][3]) != 4) return 2;
        if (sig[c][0] + sig[c][1] + sig[c][2] + sig[c][3] != D || sig[c][0] < 0 || sig[c][1] < 0 || sig[c][2] < 0 || sig[c][3] < 0){ printf("bad dealer rule row %d\n", c); return 2; } }
    for (int t = 0; t < 4; t++) for (int i = 0; i < n; i++) for (int h = 0; h < (1 << i); h++){ int a, b, c; u64 m; if (fscanf(f, "%d %d %d %llx", &a, &b, &c, &m) != 4 || a != t || b != i || c != h) return 2; one[t][i][h] = m; }
    fclose(f);
    i64 P58 = 1; for (int k = 0; k < n - 1; k++) P58 *= 58 - k;
    i64 P59 = 59 * P58;
    static i64 VAL[NC][4]; i128 seat[6] = {0, 0, 0, 0, 0, 0};
    i64 bad = 0, ties = 0, sets = 0, zero_mismatch = 0, dealer_sets = 0, dealer_bad = 0; i64 mn = -1, md = 1; int loc[4] = {0, 0, 0, 0};
    i128 mass = 0; FILE *df = dump ? fopen(dump, "w") : NULL;
    for (int t = 0; t < 4; t++){
        memset(cw, 0, sizeof cw); memset(ww, 0, sizeof ww); memset(c0, 0, sizeof c0); memset(cd, 0, sizeof cd); memset(wd, 0, sizeof wd);
        if (naive) run_naive(t); else run_agg(t);
        if (df){ for (int k = 0; k < n - 1; k++) for (int h = 0; h < (1 << k); h++) for (int c = 0; c < NC; c++) fprintf(df, "%d %d %d %d %lld %lld\n", t, k, h, c, cw[k][h][c], ww[k][h][c]);
                 for (int h = 0; h < (1 << (n - 1)); h++) for (int c = 0; c < NC; c++) fprintf(df, "%d D %d %d %lld %lld\n", t, h, c, cd[h][c], wd[h][c]); }
        /* (i) bids of seats 0..n-2 */
        for (int k = 0; k < n - 1; k++) for (int h = 0; h < (1 << k); h++) for (int c = 0; c < NC; c++){
            i64 cn = cw[k][h][c], wn = ww[k][h][c];
            if ((cn == 0) != (c0[k][h][c] == 0)) zero_mismatch++;
            if (k == 0) mass += cn;
            if (cn == 0) continue;
            sets++;
            int b = (int)((one[t][k][h] >> c) & 1); i64 d = 7 * wn - 3 * cn;
            if (d == 0) ties++; else if ((d > 0) != b) bad++;
            i64 ad = d < 0 ? -d : d; if (mn < 0 || (i128)ad * md < (i128)mn * (7 * cn)){ mn = ad; md = 7 * cn; loc[0] = t; loc[1] = k; loc[2] = h; loc[3] = c; }
            seat[k] += b ? 40 * wn - 10 * cn : 20 * cn - 30 * wn;
        }
        /* dealer: bid sets and value of naming t */
        for (int c = 0; c < NC; c++){ i64 v = 0, tot = 0;
            for (int h = 0; h < (1 << (n - 1)); h++){ i64 cn = cd[h][c], wn = wd[h][c]; tot += cn; if (!cn) continue; v += best(cn, wn);
                if (sig[c][t]){ dealer_sets++; int b = (int)((one[t][n - 1][h] >> c) & 1); i64 d = 7 * wn - 3 * cn;
                    if (d == 0) ties++; else if ((d > 0) != b) dealer_bad++;
                    i64 ad = d < 0 ? -d : d; if (mn < 0 || (i128)ad * md < (i128)mn * (7 * cn)){ mn = ad; md = 7 * cn; loc[0] = t; loc[1] = n - 1; loc[2] = h; loc[3] = c; }
                    seat[n - 1] += (i128)sig[c][t] * (b ? 40 * wn - 10 * cn : 20 * cn - 30 * wn); } }
            if (tot != P58){ printf("count error: dealer card %d trump %d total %lld\n", c, t, tot); return 3; }
            VAL[c][t] = v; }
    }
    if (df) fclose(df);
    if (mass != (i128)D * P59){ printf("mass error\n"); return 3; }
    /* (ii) dealer's suit choice */
    i64 maxgain = 0, minmargin = -1; int gain_pairs = 0, indiff = 0;
    for (int c = 0; c < NC; c++){ i64 mx = VAL[c][0]; for (int t = 1; t < 4; t++) if (VAL[c][t] > mx) mx = VAL[c][t];
        i64 smin = -1, omax = -1;
        for (int t = 0; t < 4; t++){ if (sig[c][t]){ if (mx - VAL[c][t] > maxgain) maxgain = mx - VAL[c][t]; if (VAL[c][t] < mx) gain_pairs++; if (smin < 0 || VAL[c][t] < smin) smin = VAL[c][t]; } else if (VAL[c][t] > omax) omax = VAL[c][t]; }
        if (omax >= 0){ if (smin == omax) indiff++; if (minmargin < 0 || smin - omax < minmargin) minmargin = smin - omax; } }
    printf("profile %s  n=%d  mode=%s\n", argv[1], n, naive ? "naive (all n cards enumerated)" : "aggregated dealer");
    printf("  information sets with positive probability: %lld (seats 1..n-1) + %lld (dealer, on his rule's support)\n", sets, dealer_sets);
    printf("  bids that are not a best response: %lld + %lld (dealer);  exact ties at 3/7: %lld;  reachability mismatches: %lld\n", bad, dealer_bad, ties, zero_mismatch);
    printf("  smallest |posterior - 3/7|: "); prfrac(mn, md); printf(" = %.6f  (suit %d named, seat %d, history bits %d, card %d)\n", (double)mn / md, loc[0], loc[1] + 1, loc[2], loc[3]);
    printf("  dealer's largest gain from naming another suit: "); prfrac(maxgain, P58); printf(" points (%d card-suit pairs in the support that are not optimal)\n", gain_pairs);
    printf("  dealer types exactly indifferent between their rule and a suit outside it: %d;  smallest margin over an outside suit: %.6f points\n", indiff, (double)minmargin / P58);
    printf("  seat values, Wizard turned up:"); for (int i = 0; i < n; i++) printf(" %.6f", (double)seat[i] / ((double)D * P59)); printf("\n  exact:");
    for (int i = 0; i < n; i++){ putchar(' '); prfrac(seat[i], (i128)D * P59); } printf("\n");
    printf("  VERDICT: %s\n", (bad == 0 && dealer_bad == 0 && maxgain == 0 && zero_mismatch == 0) ? "EQUILIBRIUM (exact)" : "NOT an equilibrium");
    return 0;
}
