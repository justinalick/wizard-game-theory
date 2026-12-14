/* fam.c -- referee2/r1: three players, family F of REPORT.md Section 3.
 * One "cell" per pair (w, j), 0 <= w, j <= D: after suit 0 (spades) is named the
 * dealer holds one of the 13 spades with weight D, one of the 3 Wizards with weight
 * w, or one of the 4 Jesters with weight j (weights in units of 1/D).
 *
 * For each cell: forward induction for seat 1, seat 2 and the dealer by PLAIN
 * enumeration of all 59*58*57 ordered deals (winner_plain on the complete trick),
 * three passes. Exact integers only.
 *
 *   ./fam D > cells_D.txt
 * Output, one line per cell:
 *   C w j M0 M1_0 M1_1 MD_0 MD_1 MD_2 MD_3 ties_others ties_dealer G0 G1 U_0 ... U_58
 *     M*      bid masks (hex) of seat 1, seat 2 after pass / after bid, dealer after h = 0..3
 *     ties_*  information sets of positive probability with posterior exactly 3/7
 *             (dealer: only cards that name the suit with positive weight)
 *     G0, G1  sum over the information sets of seat 1 / seat 2 of the weighted score,
 *             i.e. (expected score contribution of this suit) * D * 59*58*57
 *     U_d     dealer holding card d: (expected score of naming this suit and bidding
 *             optimally) * 58*57, for every card d (also cards of the other suits)
 */
#include <stdio.h>
#include <stdlib.h>
#include "rules.h"

int main(int argc, char **argv)
{
    if (argc < 2) return 2;
    int D = atoi(argv[1]);
    static int win[NC][NC][NC]; /* winner of every ordered trick, trump 0, computed once */
    for (int a = 0; a < NC; a++) for (int b = 0; b < NC; b++) for (int d = 0; d < NC; d++) {
        if (a == b || a == d || b == d) continue;
        int cards[3] = {a, b, d};
        win[a][b][d] = winner_plain(cards, 3, 0);
    }
    for (int w = 0; w <= D; w++) for (int j = 0; j <= D; j++) {
        long long x[NC];
        for (int c = 0; c < NC; c++) x[c] = c < 13 ? D : (c < 52 ? 0 : (c < 55 ? w : j));
        long long N0[NC] = {0}, W0[NC] = {0}, N1[2][NC] = {{0}}, W1[2][NC] = {{0}}, ND[4][NC] = {{0}}, WD[4][NC] = {{0}};
        u64 M0 = 0, M1[2] = {0, 0}, MD[4] = {0, 0, 0, 0};
        int ties_o = 0, ties_d = 0;
        /* pass 1: seat 1 */
        for (int a = 0; a < NC; a++) for (int b = 0; b < NC; b++) { if (b == a) continue;
            for (int d = 0; d < NC; d++) { if (d == a || d == b || !x[d]) continue;
                N0[a] += x[d]; if (win[a][b][d] == 0) W0[a] += x[d]; } }
        for (int c = 0; c < NC; c++) if (N0[c] > 0) {
            if (7 * W0[c] > 3 * N0[c]) M0 |= BIT(c); else if (7 * W0[c] == 3 * N0[c]) ties_o++; }
        /* pass 2: seat 2 */
        for (int a = 0; a < NC; a++) { int h = (int)((M0 >> a) & 1);
            for (int b = 0; b < NC; b++) { if (b == a) continue;
                for (int d = 0; d < NC; d++) { if (d == a || d == b || !x[d]) continue;
                    N1[h][b] += x[d]; if (win[a][b][d] == 1) W1[h][b] += x[d]; } } }
        for (int h = 0; h < 2; h++) for (int c = 0; c < NC; c++) if (N1[h][c] > 0) {
            if (7 * W1[h][c] > 3 * N1[h][c]) M1[h] |= BIT(c); else if (7 * W1[h][c] == 3 * N1[h][c]) ties_o++; }
        /* pass 3: dealer (unweighted: he knows his card) */
        for (int a = 0; a < NC; a++) { int h0 = (int)((M0 >> a) & 1);
            for (int b = 0; b < NC; b++) { if (b == a) continue;
                int h = h0 | ((int)((M1[h0] >> b) & 1) << 1);
                for (int d = 0; d < NC; d++) { if (d == a || d == b) continue;
                    ND[h][d]++; if (win[a][b][d] == 2) WD[h][d]++; } } }
        long long U[NC];
        for (int d = 0; d < NC; d++) { U[d] = 0;
            for (int h = 0; h < 4; h++) { if (!ND[h][d]) continue;
                long long e1 = 40 * WD[h][d] - 10 * ND[h][d], e0 = 20 * ND[h][d] - 30 * WD[h][d];
                U[d] += e1 > e0 ? e1 : e0;
                if (e1 > e0) MD[h] |= BIT(d);
                if (e1 == e0 && x[d] > 0) ties_d++; } }
        long long G0 = 0, G1 = 0;
        for (int c = 0; c < NC; c++) G0 += ((M0 >> c) & 1) ? 40 * W0[c] - 10 * N0[c] : 20 * N0[c] - 30 * W0[c];
        for (int h = 0; h < 2; h++) for (int c = 0; c < NC; c++)
            G1 += ((M1[h] >> c) & 1) ? 40 * W1[h][c] - 10 * N1[h][c] : 20 * N1[h][c] - 30 * W1[h][c];
        printf("C %d %d %llx %llx %llx %llx %llx %llx %llx %d %d %lld %lld", w, j,
               (unsigned long long)M0, (unsigned long long)M1[0], (unsigned long long)M1[1],
               (unsigned long long)MD[0], (unsigned long long)MD[1], (unsigned long long)MD[2], (unsigned long long)MD[3],
               ties_o, ties_d, G0, G1);
        for (int d = 0; d < NC; d++) printf(" %lld", U[d]);
        printf("\n");
    }
    return 0;
}
