/* alldeal3.c -- referee2/r1: three players, round 1, the turn-ups that are NOT a
 * Wizard (52 suited cards, 4 Jesters). There is no decision before the bidding, so
 * forward induction gives the bids. Plain enumeration of all 59*58*57 ordered deals,
 * three passes per turn-up, exact integers. Used only to recompute the all-deal
 * values of convention A that REPORT.md Section 3.3 takes from r1exact/seat_values.csv.
 *
 * Card ids here are those of shared/wizard.h: 0..51 suited (suit = id/13, rank = id%13),
 * 52..55 Wizards, 56..59 Jesters. The winner function below is my own; `./alldeal3 test`
 * compares it with shared/wizard.h on random tricks, including no-trump tricks.
 *
 * Output: for each kind of turn-up the three sums S_i = sum over deals of the score of
 * seat i (so value = S_i / (59*58*57)), and the number of exact 3/7 ties met.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../../shared/wizard.h"

static int W60(int c) { return c >= 52 && c <= 55; }
/* trump = -1: no trump */
static int winner60(const int *cards, int n, int trump)
{
    int i, best = -1, br = -1, led = -1;
    for (i = 0; i < n; i++) if (W60(cards[i])) return i;
    if (trump >= 0)
        for (i = 0; i < n; i++) { int c = cards[i]; if (c < 52 && c / 13 == trump && c % 13 > br) { br = c % 13; best = i; } }
    if (best >= 0) return best;
    for (i = 0; i < n; i++) if (cards[i] < 52) { led = cards[i] / 13; break; }
    if (led < 0) return 0;
    for (i = 0; i < n; i++) { int c = cards[i]; if (c < 52 && c / 13 == led && c % 13 > br) { br = c % 13; best = i; } }
    return best;
}

static long long S[3];
static long ties;
static void solve(int up, int trump)
{
    static signed char win[60][60][60];
    long long N0[60] = {0}, W0[60] = {0}, N1[2][60], W1[2][60], N2[4][60], W2[4][60];
    unsigned long long M0 = 0, M1[2] = {0, 0}, M2[4] = {0, 0, 0, 0};
    memset(N1, 0, sizeof N1); memset(W1, 0, sizeof W1); memset(N2, 0, sizeof N2); memset(W2, 0, sizeof W2);
    for (int a = 0; a < 60; a++) for (int b = 0; b < 60; b++) for (int d = 0; d < 60; d++) {
        if (a == up || b == up || d == up || a == b || a == d || b == d) continue;
        int cards[3] = {a, b, d};
        win[a][b][d] = (signed char)winner60(cards, 3, trump);
        N0[a]++; if (win[a][b][d] == 0) W0[a]++;
    }
    for (int c = 0; c < 60; c++) if (N0[c]) { if (7 * W0[c] > 3 * N0[c]) M0 |= 1ULL << c; else if (7 * W0[c] == 3 * N0[c]) ties++; }
    for (int a = 0; a < 60; a++) for (int b = 0; b < 60; b++) for (int d = 0; d < 60; d++) {
        if (a == up || b == up || d == up || a == b || a == d || b == d) continue;
        int h = (int)((M0 >> a) & 1);
        N1[h][b]++; if (win[a][b][d] == 1) W1[h][b]++;
    }
    for (int h = 0; h < 2; h++) for (int c = 0; c < 60; c++) if (N1[h][c]) {
        if (7 * W1[h][c] > 3 * N1[h][c]) M1[h] |= 1ULL << c; else if (7 * W1[h][c] == 3 * N1[h][c]) ties++; }
    for (int a = 0; a < 60; a++) for (int b = 0; b < 60; b++) for (int d = 0; d < 60; d++) {
        if (a == up || b == up || d == up || a == b || a == d || b == d) continue;
        int h0 = (int)((M0 >> a) & 1), h = h0 | ((int)((M1[h0] >> b) & 1) << 1);
        N2[h][d]++; if (win[a][b][d] == 2) W2[h][d]++;
    }
    for (int h = 0; h < 4; h++) for (int c = 0; c < 60; c++) if (N2[h][c]) {
        if (7 * W2[h][c] > 3 * N2[h][c]) M2[h] |= 1ULL << c; else if (7 * W2[h][c] == 3 * N2[h][c]) ties++; }
    S[0] = S[1] = S[2] = 0;
    for (int c = 0; c < 60; c++) S[0] += ((M0 >> c) & 1) ? 40 * W0[c] - 10 * N0[c] : 20 * N0[c] - 30 * W0[c];
    for (int h = 0; h < 2; h++) for (int c = 0; c < 60; c++) S[1] += ((M1[h] >> c) & 1) ? 40 * W1[h][c] - 10 * N1[h][c] : 20 * N1[h][c] - 30 * W1[h][c];
    for (int h = 0; h < 4; h++) for (int c = 0; c < 60; c++) S[2] += ((M2[h] >> c) & 1) ? 40 * W2[h][c] - 10 * N2[h][c] : 20 * N2[h][c] - 30 * W2[h][c];
}

int main(int argc, char **argv)
{
    if (argc > 1 && !strcmp(argv[1], "test")) {
        unsigned long long s = 88172645463325252ULL; long bad = 0, N = 2000000;
        for (long it = 0; it < N; it++) {
            int d[60], cards[6];
            for (int i = 0; i < 60; i++) d[i] = i;
            s ^= s << 13; s ^= s >> 7; s ^= s << 17;
            int n = 3 + (int)((s >> 20) % 4), trump = (int)((s >> 30) % 5) - 1, pool = ((s >> 40) & 1) ? 60 : 14;
            if (pool == 14) for (int i = 0; i < 8; i++) { int t = d[i]; d[i] = d[52 + i]; d[52 + i] = t; }
            for (int i = 0; i < n; i++) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; int j = i + (int)((s >> 11) % (unsigned)(pool - i)); int t = d[i]; d[i] = d[j]; d[j] = t; cards[i] = d[i]; }
            wiz_trick t; wiz_trick_init(&t);
            for (int i = 0; i < n; i++) wiz_trick_play(&t, cards[i]);
            if (wiz_trick_winner(&t, trump) != winner60(cards, n, trump)) bad++;
        }
        printf("winner60 vs shared/wizard.h on %ld random tricks (trump -1..3): mismatches %ld\n", N, bad);
        return bad != 0;
    }
    long long suited[3] = {0, 0, 0};
    ties = 0;
    for (int r = 0; r < 13; r++) { /* turn-up = rank r of suit 0; the other suits are the same by symmetry */
        solve(r, 0);
        for (int i = 0; i < 3; i++) suited[i] += S[i];
    }
    printf("suited13 %lld %lld %lld ties %ld\n", suited[0], suited[1], suited[2], ties);
    ties = 0;
    solve(56, -1);
    printf("jester %lld %lld %lld ties %ld\n", S[0], S[1], S[2], ties);
    return 0;
}
