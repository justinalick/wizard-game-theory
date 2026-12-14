/* rv.c -- referee2/r1: exact count tables for round 1 of Wizard after a Wizard
 * turn-up, by three independent engines, plus a forward-induction builder.
 *
 *   ./rv m1 profile.txt  > tables     prefix enumeration, closed-form completion
 *   ./rv m2 profile.txt  > tables     plain enumeration of ALL ordered n-card deals
 *   ./rv m3 profile.txt  > tables     no deal enumeration: counts of systems of
 *                                     distinct representatives by a DP over cards
 *   ./rv build rule.txt  > profile    forward induction (engine m3) for a dealer rule
 *                                     (rule.txt: "n D" + 59 lines "w0 w1 w2 w3");
 *                                     build1: the same, exact ties resolved to bid 1
 *   ./rv sample profile.txt t i h c   plain enumeration of ONE information set
 *                                     (i = n-1: dealer holding c after full history h)
 *
 * Table format (all engines, same order, so outputs can be compared with cmp):
 *   S t i h c NU NW WW   seat i < n-1 holds c after history h, suit t named:
 *                        NU = number of ordered deals consistent with (c,h), any dealer card
 *                        NW = the same, each deal weighted by w_t(dealer card)
 *                        WW = weighted number of those deals that seat i wins
 *   D t h d ND WD        dealer holds d, named t, heard h: number of ordered
 *                        (n-1)-card deals of the others giving h, and those he wins
 * All arithmetic is in unsigned 64-bit integers; an overflow guard is in main().
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rules.h"

static int n, D;
static int X[NC][4];
static u64 MASK[4][6][32];
static u64 T_NU[4][5][16][NC], T_NW[4][5][16][NC], T_WW[4][5][16][NC];
static u64 T_ND[4][32][NC], T_WD[4][32][NC];
static u64 FF[64][8]; /* falling factorial a(a-1)...(a-m+1) */

static void die(const char *m) { fprintf(stderr, "rv: %s\n", m); exit(2); }

static void read_profile(const char *path, int need_masks)
{
    FILE *f = fopen(path, "r");
    if (!f) die("cannot open profile");
    if (fscanf(f, "%d %d", &n, &D) != 2) die("bad header");
    if (n < 3 || n > 6 || D < 1) die("bad n or D");
    for (int c = 0; c < NC; c++) {
        int s = 0;
        for (int t = 0; t < 4; t++) {
            if (fscanf(f, "%d", &X[c][t]) != 1) die("bad dealer rule");
            if (X[c][t] < 0) die("negative weight");
            s += X[c][t];
        }
        if (s != D) die("dealer rule row does not sum to D");
    }
    memset(MASK, 0, sizeof MASK);
    if (!need_masks) { fclose(f); return; }
    static unsigned char seen[4][6][32];
    memset(seen, 0, sizeof seen);
    int t, i, h; unsigned long long m; long lines = 0;
    while (fscanf(f, "%d %d %d %llx", &t, &i, &h, &m) == 4) {
        if (t < 0 || t > 3 || i < 0 || i >= n || h < 0 || h >= (1 << i)) die("bad mask line");
        if (m & ~ALLC) die("mask has bits above card 58");
        if (seen[t][i][h]) die("duplicate mask line");
        seen[t][i][h] = 1; MASK[t][i][h] = m; lines++;
    }
    if (lines != 4L * ((1 << n) - 1)) die("wrong number of mask lines");
    fclose(f);
}

static void dump_tables(void)
{
    for (int t = 0; t < 4; t++)
        for (int i = 0; i < n - 1; i++)
            for (int h = 0; h < (1 << i); h++)
                for (int c = 0; c < NC; c++)
                    printf("S %d %d %d %d %llu %llu %llu\n", t, i, h, c,
                           (unsigned long long)T_NU[t][i][h][c],
                           (unsigned long long)T_NW[t][i][h][c],
                           (unsigned long long)T_WW[t][i][h][c]);
    for (int t = 0; t < 4; t++)
        for (int h = 0; h < (1 << (n - 1)); h++)
            for (int d = 0; d < NC; d++)
                printf("D %d %d %d %llu %llu\n", t, h, d,
                       (unsigned long long)T_ND[t][h][d], (unsigned long long)T_WD[t][h][d]);
}

/* =====================================================================
 * Engine m1: enumerate ordered prefixes (c_0..c_i); the seats after i are
 * summed in closed form. For the dealer: enumerate (n-1)-prefixes, classify
 * by (history, trick state), and read his counts off the class sizes.
 * ===================================================================== */
static int g_t;
static u64 Xtot, XB[NST];
static int NB[NST];
static u64 PC[5][16][NC], SX[5][16][NC], WWa[5][16][NC];
static u64 CNT[32][NST], CONT[32][NC];
static int m1cards[8];

static void m1_rec(int i, u64 used, int h, int s, u64 xs)
{
    const int t = g_t;
    if (i > 4 || h > 15) return; /* never true (n <= 6); bounds the arrays for the compiler */
    const u64 Mi = MASK[t][i][h];
    if (i < n - 2) {
        const int m = n - 2 - i;
        for (int c = 0; c < NC; c++) {
            if ((used >> c) & 1) continue;
            int ns = TR[s][c];
            int lead = BT[s][c] || i == 0;
            u64 xs2 = xs + (u64)X[c][t];
            PC[i][h][c]++;
            SX[i][h][c] += xs2;
            if (lead) {
                int nsafe = NC - NB[ns] - (i + 1);
                if (nsafe >= 1) WWa[i][h][c] += (Xtot - XB[ns] - xs2) * FF[nsafe - 1][m];
            }
            m1cards[i] = c;
            m1_rec(i + 1, used | BIT(c), h | (int)(((Mi >> c) & 1) << i), ns, xs2);
        }
    } else { /* i == n-2: last non-dealer seat */
        int avail = NC - i;
        int cnt1 = __builtin_popcountll(Mi & ~used & ALLC);
        int cnt0 = avail - cnt1;
        for (int j = 0; j < i; j++) {
            CONT[h | (1 << i)][m1cards[j]] += (u64)cnt1;
            CONT[h][m1cards[j]] += (u64)cnt0;
        }
        u64 *pc = PC[i][h], *sx = SX[i][h], *ww = WWa[i][h];
        const int *tr = TR[s];
        const unsigned char *bt = BT[s];
        for (int c = 0; c < NC; c++) {
            if ((used >> c) & 1) continue;
            int ns = tr[c];
            u64 xs2 = xs + (u64)X[c][t];
            pc[c]++;
            sx[c] += xs2;
            if (bt[c] || i == 0) ww[c] += Xtot - XB[ns] - xs2;
            CNT[h | (int)(((Mi >> c) & 1) << i)][ns]++;
        }
    }
}

static void engine_m1(void)
{
    for (int t = 0; t < 4; t++) {
        g_t = t;
        build_sm(t);
        Xtot = 0;
        for (int c = 0; c < NC; c++) Xtot += (u64)X[c][t];
        for (int s = 0; s < NST; s++) {
            XB[s] = 0; NB[s] = __builtin_popcountll(BSET[s]);
            for (int c = 0; c < NC; c++) if ((BSET[s] >> c) & 1) XB[s] += (u64)X[c][t];
        }
        memset(PC, 0, sizeof PC); memset(SX, 0, sizeof SX); memset(WWa, 0, sizeof WWa);
        memset(CNT, 0, sizeof CNT); memset(CONT, 0, sizeof CONT);
        m1_rec(0, 0, 0, ST_NONE, 0);
        for (int i = 0; i < n - 1; i++)
            for (int h = 0; h < (1 << i); h++)
                for (int c = 0; c < NC; c++) {
                    T_NU[t][i][h][c] = PC[i][h][c] * FF[58 - i][n - 1 - i];
                    T_NW[t][i][h][c] = (PC[i][h][c] * Xtot - SX[i][h][c]) * FF[57 - i][n - 2 - i];
                    T_WW[t][i][h][c] = WWa[i][h][c];
                }
        /* the last non-dealer card itself is contained in its own prefixes */
        int i = n - 2;
        for (int h = 0; h < (1 << i); h++)
            for (int c = 0; c < NC; c++) {
                int b = (int)((MASK[t][i][h] >> c) & 1);
                CONT[h | (b << i)][c] += PC[i][h][c];
            }
        for (int hf = 0; hf < (1 << (n - 1)); hf++) {
            u64 tot = 0;
            for (int s = 0; s < NST; s++) tot += CNT[hf][s];
            for (int d = 0; d < NC; d++) {
                u64 w = 0;
                for (int s = 0; s < NST; s++) if ((BSET[s] >> d) & 1) w += CNT[hf][s];
                T_ND[t][hf][d] = tot - CONT[hf][d];
                T_WD[t][hf][d] = w;
            }
        }
    }
}

/* =====================================================================
 * Engine m2: plain enumeration of every ordered deal of n distinct cards,
 * winner by winner_plain() on the complete trick. No aggregation except that
 * the per-seat deal counters are bumped once per dealer loop.
 * ===================================================================== */
static int m2cards[8], m2h[8];
static void m2_rec(int i, u64 used, int h)
{
    const int t = g_t;
    if (i == n - 1) {
        u64 cnt = 0, sw = 0;
        for (int d = 0; d < NC; d++) {
            if ((used >> d) & 1) continue;
            m2cards[n - 1] = d;
            int w = winner_plain(m2cards, n, t);
            u64 x = (u64)X[d][t];
            cnt++; sw += x;
            T_ND[t][h][d]++;
            if (w == n - 1) T_WD[t][h][d]++;
            else T_WW[t][w][m2h[w]][m2cards[w]] += x;
        }
        for (int j = 0; j < n - 1; j++) {
            T_NU[t][j][m2h[j]][m2cards[j]] += cnt;
            T_NW[t][j][m2h[j]][m2cards[j]] += sw;
        }
        return;
    }
    const u64 Mi = MASK[t][i][h];
    m2h[i] = h;
    for (int c = 0; c < NC; c++) {
        if ((used >> c) & 1) continue;
        m2cards[i] = c;
        m2_rec(i + 1, used | BIT(c), h | (int)(((Mi >> c) & 1) << i));
    }
}
static void engine_m2(void)
{
    for (int t = 0; t < 4; t++) { g_t = t; m2_rec(0, 0, 0); }
}

/* =====================================================================
 * Engine m3: no enumeration of deals. Every table entry is a (weighted)
 * number of injective maps seat -> card with seat j's card in a set A[j]
 * ("systems of distinct representatives"), computed by a DP that runs over
 * the cards and keeps, for each subset of seats, the number of ways those
 * seats have been filled.
 * ===================================================================== */
/* seats: m sets A[0..m-1]; di = index of the dealer among them or -1;
 * wt[c] = weight of card c at the dealer's seat; cards in excl are removed. */
static u64 sdr(int m, const u64 *A, int di, const int *wt, u64 excl)
{
    u64 dp[64];
    int full = (1 << m) - 1;
    for (int k = 1; k <= full; k++) dp[k] = 0;
    dp[0] = 1;
    for (int e = 0; e < NC; e++) {
        if ((excl >> e) & 1) continue;
        int fit = 0;
        for (int k = 0; k < m; k++) fit |= (int)((A[k] >> e) & 1) << k;
        if (!fit) continue;
        u64 w = di >= 0 ? (u64)wt[e] : 1;
        for (int mask = full; mask >= 0; mask--) {
            u64 v = dp[mask];
            if (!v) continue;
            int av = fit & ~mask;
            while (av) {
                int b = av & -av; av ^= b;
                dp[mask | b] += (di >= 0 && b == (1 << di)) ? v * w : v;
            }
        }
    }
    return dp[full];
}

static int ONES[NC];
/* set of cards with which seat j makes bid bit b after the history bits below j of h */
static inline u64 bidset(int t, int j, int h)
{
    u64 M = MASK[t][j][h & ((1 << j) - 1)];
    return ((h >> j) & 1) ? M : (ALLC & ~M);
}
/* counts for one information set of a non-dealer seat i */
static void m3_seat(int t, int i, int h, int c, u64 *nu, u64 *nw, u64 *ww)
{
    u64 A[6], B[6], C[6];
    int wt[NC];
    for (int e = 0; e < NC; e++) wt[e] = X[e][t];
    /* free seats: all j != i, in seat order; the dealer is the last one */
    int idx[6], m = 0;
    for (int j = 0; j < n; j++) {
        if (j == i) continue;
        A[m] = j < i ? bidset(t, j, h) : ALLC;
        idx[m++] = j;
    }
    *nu = sdr(m, A, m - 1, ONES, BIT(c));
    *nw = sdr(m, A, m - 1, wt, BIT(c));
    u64 w = 0;
    int nk = win_cases(t, i, c);
    for (int k = 0; k < nk; k++) {
        if (!win_sets(t, n, i, c, k, C)) continue;
        for (int q = 0; q < m; q++) B[q] = A[q] & C[idx[q]];
        w += sdr(m, B, m - 1, wt, BIT(c));
    }
    *ww = w;
}
/* counts for one information set of the dealer */
static void m3_dealer(int t, int hf, int d, u64 *nd, u64 *wd)
{
    u64 A[6], B[6], C[6];
    int m = n - 1;
    for (int j = 0; j < m; j++) A[j] = bidset(t, j, hf);
    *nd = sdr(m, A, -1, ONES, BIT(d));
    u64 w = 0;
    int nk = win_cases(t, n - 1, d);
    for (int k = 0; k < nk; k++) {
        if (!win_sets(t, n, n - 1, d, k, C)) continue;
        for (int q = 0; q < m; q++) B[q] = A[q] & C[q];
        w += sdr(m, B, -1, ONES, BIT(d));
    }
    *wd = w;
}
static void engine_m3(void)
{
    for (int t = 0; t < 4; t++) {
        for (int i = 0; i < n - 1; i++)
            for (int h = 0; h < (1 << i); h++)
                for (int c = 0; c < NC; c++)
                    m3_seat(t, i, h, c, &T_NU[t][i][h][c], &T_NW[t][i][h][c], &T_WW[t][i][h][c]);
        for (int hf = 0; hf < (1 << (n - 1)); hf++)
            for (int d = 0; d < NC; d++)
                m3_dealer(t, hf, d, &T_ND[t][hf][d], &T_WD[t][hf][d]);
    }
}

/* =====================================================================
 * Builder: forward induction. Seat by seat, bid 1 exactly when 7*WW > 3*NW
 * at an information set of positive probability; mask 0 elsewhere. The
 * dealer's mask holds his optimal bid for every card and every history that the
 * others' rules can produce, whether or not that card names the suit.
 * Exact ties are reported on stderr and resolved to bid 0.
 * ===================================================================== */
static int g_tie1 = 0; /* build1: resolve exact ties of seats 1..n-1 to bid 1 instead of bid 0 */
static void build_profile(void)
{
    long ties = 0;
    for (int t = 0; t < 4; t++) {
        for (int i = 0; i < n - 1; i++)
            for (int h = 0; h < (1 << i); h++) {
                u64 M = 0;
                for (int c = 0; c < NC; c++) {
                    u64 nu, nw, ww;
                    m3_seat(t, i, h, c, &nu, &nw, &ww);
                    if (nw == 0) continue;
                    if (7 * ww > 3 * nw) M |= BIT(c);
                    else if (7 * ww == 3 * nw) {
                        ties++;
                        if (g_tie1) M |= BIT(c);
                        fprintf(stderr, "TIE suit %d seat %d history %d card %d\n", t, i, h, c);
                    }
                }
                MASK[t][i][h] = M;
            }
        for (int hf = 0; hf < (1 << (n - 1)); hf++) {
            u64 M = 0;
            for (int d = 0; d < NC; d++) {
                /* theory2's files carry the dealer's optimal bid for EVERY card, also for
                   cards that never name suit t (found by reading the files); do the same */
                u64 nd, wd;
                m3_dealer(t, hf, d, &nd, &wd);
                if (nd == 0) continue;
                if (7 * wd > 3 * nd) M |= BIT(d);
                else if (7 * wd == 3 * nd) {
                    ties++;
                    fprintf(stderr, "TIE suit %d dealer history %d card %d\n", t, hf, d);
                }
            }
            MASK[t][n - 1][hf] = M;
        }
    }
    printf("%d %d\n", n, D);
    for (int c = 0; c < NC; c++) printf("%d %d %d %d\n", X[c][0], X[c][1], X[c][2], X[c][3]);
    for (int t = 0; t < 4; t++)
        for (int i = 0; i < n; i++)
            for (int h = 0; h < (1 << i); h++)
                printf("%d %d %d %llx\n", t, i, h, (unsigned long long)MASK[t][i][h]);
    fprintf(stderr, "build: n=%d D=%d exact ties: %ld\n", n, D, ties);
}

/* =====================================================================
 * Sample: plain enumeration of one information set (all n cards, no
 * aggregation at all). Subtrees whose earlier bids contradict h are skipped.
 * ===================================================================== */
static int sm_t, sm_i, sm_h, sm_c;
static u64 sm_N, sm_NW, sm_W, sm_WW, sm_leaves;
static int smcards[8];
static void sample_rec(int j, u64 used, int h)
{
    const int t = sm_t;
    if (j == n) {
        int w = winner_plain(smcards, n, t);
        u64 x = (u64)X[smcards[n - 1]][t];
        sm_leaves++;
        sm_N++; sm_NW += x;
        if (w == sm_i) { sm_W++; sm_WW += x; }
        return;
    }
    if (j == sm_i) {
        /* the seat in question: card fixed; its own bid is not constrained */
        smcards[j] = sm_c;
        int b = j < n - 1 ? (int)((MASK[t][j][h] >> sm_c) & 1) : 0;
        sample_rec(j + 1, used, h | (b << j));
        return;
    }
    for (int c = 0; c < NC; c++) {
        if ((used >> c) & 1) continue;
        int hh = h;
        if (j < n - 1) {
            int b = (int)((MASK[t][j][h] >> c) & 1);
            /* seats before sm_i must reproduce the history bits; for the dealer all n-1 bits */
            int constrained = (sm_i == n - 1) ? 1 : (j < sm_i);
            if (constrained && b != ((sm_h >> j) & 1)) continue;
            hh |= b << j;
        }
        smcards[j] = c;
        sample_rec(j + 1, used | BIT(c), hh);
    }
}

int main(int argc, char **argv)
{
    if (argc < 3) die("usage: rv m1|m2|m3|build|sample file [t i h c]");
    for (int a = 0; a < 64; a++) {
        FF[a][0] = 1;
        for (int m = 1; m < 8; m++) FF[a][m] = (a - m + 1 > 0) ? FF[a][m - 1] * (u64)(a - m + 1) : 0;
    }
    for (int c = 0; c < NC; c++) ONES[c] = 1;
    const char *mode = argv[1];
    read_profile(argv[2], strncmp(mode, "build", 5) != 0);
    /* overflow guard: the largest table entry is below D * 59!/(59-n)! * 1 and the
       judge multiplies by at most 40 in Python (arbitrary precision). */
    {
        long double big = (long double)D;
        for (int k = 0; k < n; k++) big *= (59 - k);
        if (big * 8 > 1.8e19L) die("weights too large for 64-bit tables");
    }
    if (!strcmp(mode, "m1")) { engine_m1(); dump_tables(); }
    else if (!strcmp(mode, "m2")) { engine_m2(); dump_tables(); }
    else if (!strcmp(mode, "m3")) { engine_m3(); dump_tables(); }
    else if (!strcmp(mode, "build")) build_profile();
    else if (!strcmp(mode, "build1")) { g_tie1 = 1; build_profile(); }
    else if (!strcmp(mode, "sample")) {
        if (argc < 7) die("sample needs t i h c");
        sm_t = atoi(argv[3]); sm_i = atoi(argv[4]); sm_h = atoi(argv[5]); sm_c = atoi(argv[6]);
        if (sm_t < 0 || sm_t > 3 || sm_i < 0 || sm_i >= n || sm_c < 0 || sm_c >= NC) die("bad sample arguments");
        sample_rec(0, BIT(sm_c), 0);
        if (sm_i < n - 1)
            printf("S %d %d %d %d %llu %llu %llu\n", sm_t, sm_i, sm_h, sm_c,
                   (unsigned long long)sm_N, (unsigned long long)sm_NW, (unsigned long long)sm_WW);
        else
            printf("D %d %d %d %llu %llu\n", sm_t, sm_h, sm_c,
                   (unsigned long long)sm_N, (unsigned long long)sm_W);
        fprintf(stderr, "sample: %llu complete deals enumerated\n", (unsigned long long)sm_leaves);
    } else die("unknown mode");
    return 0;
}
